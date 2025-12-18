import React from 'react';
import clsx from 'clsx';

const FeatureList = [
  {
    title: 'Embodied Intelligence',
    description: (
      <>
        Learn about Physical AI systems that interact directly with the physical world
        through robotic embodiments, going beyond traditional AI that operates purely
        in digital spaces.
      </>
    ),
  },
  {
    title: 'Complete Pipeline',
    description: (
      <>
        From perception through cognition to action, understand the complete pipeline
        for creating autonomous humanoid robots with vision-language-action capabilities.
      </>
    ),
  },
  {
    title: 'Practical Implementation',
    description: (
      <>
        Real-world implementations with ROS 2, Gazebo simulation, NVIDIA Isaac,
        and complete system integration for actual humanoid robot platforms.
      </>
    ),
  },
];

function Feature({title, description}) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center padding-horiz--md">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className="features">
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}